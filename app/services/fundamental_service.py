"""
Service for fundamental analysis of cryptocurrencies.
"""
import httpx
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
from app.models.crypto import (
    FundamentalData, NewsSentiment, SocialMetrics, 
    OnChainMetrics, FundamentalAnalysis, SignalType
)
from app.core.config import settings

logger = logging.getLogger(__name__)


class FundamentalService:
    """Service for fundamental analysis calculations."""
    
    def __init__(self):
        self.coingecko_base_url = "https://api.coingecko.com/api/v3"
        self.cryptopanic_base_url = "https://cryptopanic.com/api/v1"
        self.social_base_url = "https://api.lunarcrush.com/v2"
        self.timeout = 30
        
    async def get_fundamental_data(self, symbol: str) -> FundamentalData:
        """
        Get fundamental data from CoinGecko API.
        
        Args:
            symbol: Cryptocurrency symbol (e.g., BTC, ETH)
            
        Returns:
            FundamentalData object
        """
        try:
            # Map common symbols to CoinGecko IDs
            symbol_mapping = {
                "BTC": "bitcoin", "ETH": "ethereum", "BNB": "binancecoin",
                "ADA": "cardano", "SOL": "solana", "DOT": "polkadot",
                "MATIC": "matic-network", "LINK": "chainlink", "UNI": "uniswap",
                "AVAX": "avalanche-2", "ATOM": "cosmos", "LTC": "litecoin",
                "BCH": "bitcoin-cash", "XRP": "ripple", "DOGE": "dogecoin",
                "SHIB": "shiba-inu", "TRX": "tron", "ETC": "ethereum-classic",
                "FIL": "filecoin", "NEAR": "near", "ALGO": "algorand",
                "VET": "vechain", "MANA": "decentraland", "SAND": "the-sandbox"
            }
            
            coin_id = symbol_mapping.get(symbol.upper(), symbol.lower())
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Get basic coin data
                response = await client.get(
                    f"{self.coingecko_base_url}/coins/{coin_id}",
                    params={
                        "localization": "false",
                        "tickers": "false",
                        "market_data": "true",
                        "community_data": "true",
                        "developer_data": "true",
                        "sparkline": "false"
                    }
                )
                
                if response.status_code != 200:
                    logger.warning(f"CoinGecko API error for {symbol}: {response.status_code}")
                    return self._create_default_fundamental_data(symbol)
                
                data = response.json()
                market_data = data.get("market_data", {})
                
                return FundamentalData(
                    market_cap=market_data.get("market_cap", {}).get("usd"),
                    volume_24h=market_data.get("total_volume", {}).get("usd"),
                    circulating_supply=market_data.get("circulating_supply"),
                    total_supply=market_data.get("total_supply"),
                    max_supply=market_data.get("max_supply"),
                    price_change_24h=market_data.get("price_change_percentage_24h"),
                    price_change_7d=market_data.get("price_change_percentage_7d"),
                    price_change_30d=market_data.get("price_change_percentage_30d"),
                    dominance=market_data.get("market_cap_percentage"),
                    rank=data.get("market_cap_rank"),
                    last_updated=datetime.fromtimestamp(data.get("last_updated", 0))
                )
                
        except Exception as e:
            logger.error(f"Error fetching fundamental data for {symbol}: {str(e)}")
            return self._create_default_fundamental_data(symbol)
    
    async def get_news_sentiment(self, symbol: str) -> Optional[NewsSentiment]:
        """
        Get news sentiment from CryptoPanic API.
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            NewsSentiment object or None
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.cryptopanic_base_url}/posts/",
                    params={
                        "auth_token": "free",  # Use free tier
                        "currencies": symbol,
                        "filter": "hot",
                        "public": "true"
                    }
                )
                
                if response.status_code != 200:
                    logger.warning(f"CryptoPanic API error for {symbol}: {response.status_code}")
                    return None
                
                data = response.json()
                posts = data.get("results", [])
                
                if not posts:
                    return self._create_default_news_sentiment()
                
                # Analyze sentiment based on vote counts and titles
                positive_count = 0
                negative_count = 0
                neutral_count = 0
                
                for post in posts[:20]:  # Analyze top 20 posts
                    votes = post.get("votes", {})
                    positive = votes.get("positive", 0)
                    negative = votes.get("negative", 0)
                    
                    if positive > negative:
                        positive_count += 1
                    elif negative > positive:
                        negative_count += 1
                    else:
                        neutral_count += 1
                
                total_posts = len(posts[:20])
                if total_posts == 0:
                    return self._create_default_news_sentiment()
                
                # Calculate sentiment score
                sentiment_score = (positive_count - negative_count) / total_posts
                
                if sentiment_score > 0.1:
                    sentiment_label = "positive"
                elif sentiment_score < -0.1:
                    sentiment_label = "negative"
                else:
                    sentiment_label = "neutral"
                
                return NewsSentiment(
                    sentiment_score=sentiment_score,
                    sentiment_label=sentiment_label,
                    news_count=total_posts,
                    positive_news=positive_count,
                    negative_news=negative_count,
                    neutral_news=neutral_count,
                    last_updated=datetime.now()
                )
                
        except Exception as e:
            logger.error(f"Error fetching news sentiment for {symbol}: {str(e)}")
            return self._create_default_news_sentiment()
    
    async def get_social_metrics(self, symbol: str) -> Optional[SocialMetrics]:
        """
        Get social media metrics (simulated data for now).
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            SocialMetrics object or None
        """
        try:
            # For now, return simulated data since most social APIs require paid access
            # In production, you would integrate with Twitter, Reddit, Telegram APIs
            
            # Simulate social metrics based on market cap and popularity
            market_cap_data = await self._get_market_cap_for_social(symbol)
            
            if market_cap_data:
                market_cap = market_cap_data.get("market_cap", 0)
                
                # Simulate social metrics based on market cap
                twitter_followers = int(market_cap / 1000000) * 1000  # Rough estimate
                reddit_subscribers = int(market_cap / 10000000) * 10000
                telegram_members = int(market_cap / 5000000) * 5000
                
                # Simulate sentiment scores
                twitter_sentiment = 0.2  # Slightly positive
                reddit_sentiment = 0.1   # Slightly positive
                
                return SocialMetrics(
                    twitter_followers=twitter_followers,
                    twitter_sentiment=twitter_sentiment,
                    reddit_subscribers=reddit_subscribers,
                    reddit_sentiment=reddit_sentiment,
                    telegram_members=telegram_members,
                    github_activity="High" if symbol in ["ETH", "BTC", "SOL"] else "Medium",
                    last_updated=datetime.now()
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching social metrics for {symbol}: {str(e)}")
            return None
    
    async def get_on_chain_metrics(self, symbol: str) -> Optional[OnChainMetrics]:
        """
        Get on-chain metrics (simulated data for now).
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            OnChainMetrics object or None
        """
        try:
            # For now, return simulated data since blockchain APIs require specific integrations
            # In production, you would integrate with blockchain-specific APIs
            
            # Simulate on-chain metrics
            base_metrics = {
                "BTC": {"active_addresses": 1000000, "transaction_count": 300000, "hash_rate": 500},
                "ETH": {"active_addresses": 800000, "transaction_count": 1200000, "hash_rate": 800},
                "SOL": {"active_addresses": 200000, "transaction_count": 500000, "hash_rate": 300},
                "ADA": {"active_addresses": 150000, "transaction_count": 100000, "hash_rate": 200},
                "DOT": {"active_addresses": 100000, "transaction_count": 80000, "hash_rate": 150}
            }
            
            metrics = base_metrics.get(symbol.upper(), {
                "active_addresses": 50000,
                "transaction_count": 25000,
                "hash_rate": 100
            })
            
            return OnChainMetrics(
                active_addresses=metrics["active_addresses"],
                transaction_count=metrics["transaction_count"],
                network_hash_rate=metrics["hash_rate"],
                staking_ratio=15.0 if symbol in ["ADA", "DOT", "SOL"] else 5.0,
                defi_tvl=1000000 if symbol in ["ETH", "AVAX", "SOL"] else 100000,
                last_updated=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error fetching on-chain metrics for {symbol}: {str(e)}")
            return None
    
    async def analyze_fundamentals(self, symbol: str) -> FundamentalAnalysis:
        """
        Perform comprehensive fundamental analysis.
        
        Args:
            symbol: Cryptocurrency symbol
            
        Returns:
            FundamentalAnalysis object
        """
        try:
            logger.info(f"Starting fundamental analysis for {symbol}")
            
            # Fetch all fundamental data concurrently
            tasks = [
                self.get_fundamental_data(symbol),
                self.get_news_sentiment(symbol),
                self.get_social_metrics(symbol),
                self.get_on_chain_metrics(symbol)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            fundamental_data = results[0] if not isinstance(results[0], Exception) else self._create_default_fundamental_data(symbol)
            news_sentiment = results[1] if not isinstance(results[1], Exception) else None
            social_metrics = results[2] if not isinstance(results[2], Exception) else None
            on_chain_metrics = results[3] if not isinstance(results[3], Exception) else None
            
            # Calculate overall fundamental score
            overall_score = self._calculate_fundamental_score(
                fundamental_data, news_sentiment, social_metrics, on_chain_metrics
            )
            
            # Generate signal based on score
            signal, signal_text = self._generate_fundamental_signal(overall_score)
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence_score(
                fundamental_data, news_sentiment, social_metrics, on_chain_metrics
            )
            
            analysis = FundamentalAnalysis(
                fundamental_data=fundamental_data,
                news_sentiment=news_sentiment,
                social_metrics=social_metrics,
                on_chain_metrics=on_chain_metrics,
                overall_score=overall_score,
                signal=signal,
                signal_text=signal_text,
                confidence_score=confidence_score,
                last_updated=datetime.now()
            )
            
            logger.info(f"Fundamental analysis completed for {symbol}: Score={overall_score:.2f}, Signal={signal}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error in fundamental analysis for {symbol}: {str(e)}")
            return self._create_default_fundamental_analysis(symbol)
    
    def _calculate_fundamental_score(self, fundamental_data: FundamentalData, 
                                   news_sentiment: Optional[NewsSentiment],
                                   social_metrics: Optional[SocialMetrics],
                                   on_chain_metrics: Optional[OnChainMetrics]) -> float:
        """Calculate overall fundamental score (0-100)."""
        score = 50.0  # Base score
        
        # Market cap factor (0-20 points)
        if fundamental_data.market_cap:
            if fundamental_data.market_cap > 10000000000:  # > $10B
                score += 20
            elif fundamental_data.market_cap > 1000000000:  # > $1B
                score += 15
            elif fundamental_data.market_cap > 100000000:  # > $100M
                score += 10
            elif fundamental_data.market_cap > 10000000:  # > $10M
                score += 5
        
        # Volume factor (0-15 points)
        if fundamental_data.volume_24h and fundamental_data.market_cap:
            volume_market_cap_ratio = fundamental_data.volume_24h / fundamental_data.market_cap
            if volume_market_cap_ratio > 0.1:  # High volume relative to market cap
                score += 15
            elif volume_market_cap_ratio > 0.05:
                score += 10
            elif volume_market_cap_ratio > 0.02:
                score += 5
        
        # Price change factors (0-15 points)
        if fundamental_data.price_change_24h:
            if fundamental_data.price_change_24h > 5:
                score += 5
            elif fundamental_data.price_change_24h < -5:
                score -= 5
        
        if fundamental_data.price_change_7d:
            if fundamental_data.price_change_7d > 10:
                score += 5
            elif fundamental_data.price_change_7d < -10:
                score -= 5
        
        if fundamental_data.price_change_30d:
            if fundamental_data.price_change_30d > 20:
                score += 5
            elif fundamental_data.price_change_30d < -20:
                score -= 5
        
        # News sentiment factor (0-15 points)
        if news_sentiment:
            if news_sentiment.sentiment_label == "positive":
                score += 15
            elif news_sentiment.sentiment_label == "negative":
                score -= 10
            elif news_sentiment.sentiment_label == "neutral":
                score += 5
        
        # Social metrics factor (0-10 points)
        if social_metrics:
            if social_metrics.twitter_followers and social_metrics.twitter_followers > 1000000:
                score += 5
            if social_metrics.github_activity == "High":
                score += 5
        
        # On-chain metrics factor (0-10 points)
        if on_chain_metrics:
            if on_chain_metrics.active_addresses and on_chain_metrics.active_addresses > 100000:
                score += 5
            if on_chain_metrics.transaction_count and on_chain_metrics.transaction_count > 100000:
                score += 5
        
        # Ensure score is within 0-100 range
        return max(0, min(100, score))
    
    def _generate_fundamental_signal(self, score: float) -> tuple[SignalType, str]:
        """Generate trading signal based on fundamental score."""
        if score >= 70:
            return SignalType.BUY, "Strong buy signal (Excellent fundamentals)"
        elif score >= 55:
            return SignalType.BUY, "Buy signal (Good fundamentals)"
        elif score >= 45:
            return SignalType.HOLD, "Hold signal (Neutral fundamentals)"
        elif score >= 30:
            return SignalType.SELL, "Sell signal (Poor fundamentals)"
        else:
            return SignalType.SELL, "Strong sell signal (Very poor fundamentals)"
    
    def _calculate_confidence_score(self, fundamental_data: FundamentalData,
                                  news_sentiment: Optional[NewsSentiment],
                                  social_metrics: Optional[SocialMetrics],
                                  on_chain_metrics: Optional[OnChainMetrics]) -> float:
        """Calculate confidence score based on data availability."""
        confidence = 0.0
        total_factors = 0
        
        # Fundamental data availability
        if fundamental_data.market_cap:
            confidence += 25
        if fundamental_data.volume_24h:
            confidence += 15
        if fundamental_data.price_change_24h:
            confidence += 10
        total_factors += 3
        
        # News sentiment availability
        if news_sentiment:
            confidence += 20
            total_factors += 1
        
        # Social metrics availability
        if social_metrics:
            confidence += 15
            total_factors += 1
        
        # On-chain metrics availability
        if on_chain_metrics:
            confidence += 15
            total_factors += 1
        
        # Normalize to 0-100 range
        if total_factors > 0:
            confidence = (confidence / total_factors) * 100
        
        return min(100, confidence)
    
    async def _get_market_cap_for_social(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get market cap data for social metrics calculation."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.coingecko_base_url}/simple/price",
                    params={
                        "ids": symbol.lower(),
                        "vs_currencies": "usd",
                        "include_market_cap": "true"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get(symbol.lower(), {})
                return None
                
        except Exception:
            return None
    
    def _create_default_fundamental_data(self, symbol: str) -> FundamentalData:
        """Create default fundamental data when API fails."""
        return FundamentalData(
            market_cap=None,
            volume_24h=None,
            circulating_supply=None,
            total_supply=None,
            max_supply=None,
            price_change_24h=None,
            price_change_7d=None,
            price_change_30d=None,
            dominance=None,
            rank=None,
            last_updated=datetime.now()
        )
    
    def _create_default_news_sentiment(self) -> NewsSentiment:
        """Create default news sentiment when API fails."""
        return NewsSentiment(
            sentiment_score=0.0,
            sentiment_label="neutral",
            news_count=0,
            positive_news=0,
            negative_news=0,
            neutral_news=0,
            last_updated=datetime.now()
        )
    
    def _create_default_fundamental_analysis(self, symbol: str) -> FundamentalAnalysis:
        """Create default fundamental analysis when all APIs fail."""
        return FundamentalAnalysis(
            fundamental_data=self._create_default_fundamental_data(symbol),
            news_sentiment=self._create_default_news_sentiment(),
            social_metrics=None,
            on_chain_metrics=None,
            overall_score=50.0,
            signal=SignalType.HOLD,
            signal_text="Hold signal (Insufficient data)",
            confidence_score=0.0,
            last_updated=datetime.now()
        )
